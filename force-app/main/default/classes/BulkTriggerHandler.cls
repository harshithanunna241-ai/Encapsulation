public with sharing class BulkTriggerHandler {
    public static void handleAccounts(List<Account> newRecords) {
        Set<Id> accountIds = collectIds(newRecords);
        if (accountIds.isEmpty()) {
            return;
        }

        List<Account> bulkAccounts = [
            SELECT Id, Name, Phone, Industry, Type
            FROM Account
            WHERE Id IN :accountIds
        ];

        List<Contact> relatedContacts = [
            SELECT Id, Name, AccountId
            FROM Contact
            WHERE AccountId IN :accountIds
        ];

        List<Opportunity> relatedOpportunities = [
            SELECT Id, Name, AccountId, Amount
            FROM Opportunity
            WHERE AccountId IN :accountIds
        ];

        Map<Id, Integer> contactsByAccount = countByAccountId(relatedContacts);
        Map<Id, Integer> opportunitiesByAccount = countByAccountId(relatedOpportunities);

        for (Account acc : bulkAccounts) {
            Integer contactCount = contactsByAccount.containsKey(acc.Id) ? contactsByAccount.get(acc.Id) : 0;
            Integer opportunityCount = opportunitiesByAccount.containsKey(acc.Id)
                ? opportunitiesByAccount.get(acc.Id)
                : 0;
            System.debug(
                'Bulk Account ' + acc.Name +
                ' | Contacts: ' + contactCount +
                ' | Opportunities: ' + opportunityCount
            );
        }

        System.debug('Bulk Account records in this transaction: ' + bulkAccounts.size());
    }

    public static void handleContacts(List<Contact> newRecords) {
        Set<Id> contactIds = collectIds(newRecords);
        Set<Id> accountIds = new Set<Id>();

        for (Contact con : newRecords) {
            if (con.AccountId != null) {
                accountIds.add(con.AccountId);
            }
        }

        if (contactIds.isEmpty()) {
            return;
        }

        List<Contact> bulkContacts = [
            SELECT Id, FirstName, LastName, Email, Phone, AccountId
            FROM Contact
            WHERE Id IN :contactIds
        ];

        Map<Id, Account> parentAccounts = accountIds.isEmpty()
            ? new Map<Id, Account>()
            : new Map<Id, Account>([
                SELECT Id, Name, Industry
                FROM Account
                WHERE Id IN :accountIds
            ]);

        for (Contact con : bulkContacts) {
            Account parent = parentAccounts.get(con.AccountId);
            System.debug(
                'Bulk Contact ' + con.LastName +
                ' | Account: ' + (parent == null ? 'None' : parent.Name)
            );
        }

        System.debug('Bulk Contact records in this transaction: ' + bulkContacts.size());
    }

    public static void handleOpportunities(List<Opportunity> newRecords) {
        Set<Id> opportunityIds = collectIds(newRecords);
        Set<Id> accountIds = new Set<Id>();

        for (Opportunity opp : newRecords) {
            if (opp.AccountId != null) {
                accountIds.add(opp.AccountId);
            }
        }

        if (opportunityIds.isEmpty()) {
            return;
        }

        List<Opportunity> bulkOpportunities = [
            SELECT Id, Name, StageName, Amount, CloseDate, AccountId
            FROM Opportunity
            WHERE Id IN :opportunityIds
        ];

        Map<Id, Account> parentAccounts = accountIds.isEmpty()
            ? new Map<Id, Account>()
            : new Map<Id, Account>([
                SELECT Id, Name
                FROM Account
                WHERE Id IN :accountIds
            ]);

        for (Opportunity opp : bulkOpportunities) {
            Account parent = parentAccounts.get(opp.AccountId);
            System.debug(
                'Bulk Opportunity ' + opp.Name +
                ' | Stage: ' + opp.StageName +
                ' | Account: ' + (parent == null ? 'None' : parent.Name)
            );
        }

        System.debug('Bulk Opportunity records in this transaction: ' + bulkOpportunities.size());
    }

    private static Set<Id> collectIds(List<SObject> records) {
        Set<Id> recordIds = new Set<Id>();
        if (records == null) {
            return recordIds;
        }
        for (SObject record : records) {
            if (record.Id != null) {
                recordIds.add(record.Id);
            }
        }
        return recordIds;
    }

    private static Map<Id, Integer> countByAccountId(List<SObject> records) {
        Map<Id, Integer> counts = new Map<Id, Integer>();
        for (SObject record : records) {
            Id accountId = (Id) record.get('AccountId');
            if (accountId == null) {
                continue;
            }
            Integer current = counts.containsKey(accountId) ? counts.get(accountId) : 0;
            counts.put(accountId, current + 1);
        }
        return counts;
    }
}
