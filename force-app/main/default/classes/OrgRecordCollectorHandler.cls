public with sharing class OrgRecordCollectorHandler {
    @AuraEnabled(cacheable=true)
    public static List<Account> collectOrgRecords() {
        List<Account> orgAccounts = [
            SELECT Id, Name, Phone, Industry, Type, CreatedDate
            FROM Account
            ORDER BY CreatedDate DESC
            LIMIT 10000
        ];

        System.debug('Account records in the org: ' + orgAccounts.size());
        return orgAccounts;
    }

    @AuraEnabled(cacheable=true)
    public static List<Contact> collectOrgContacts() {
        List<Contact> orgContacts = [
            SELECT Id, FirstName, LastName, Name, Email, Phone, AccountId, Account.Name, CreatedDate
            FROM Contact
            ORDER BY CreatedDate DESC
            LIMIT 10000
        ];

        System.debug('Contact records in the org: ' + orgContacts.size());
        return orgContacts;
    }

    @AuraEnabled(cacheable=true)
    public static List<Opportunity> collectOrgOpportunities() {
        List<Opportunity> orgOpportunities = [
            SELECT Id, Name, StageName, Amount, CloseDate, AccountId, Account.Name, CreatedDate
            FROM Opportunity
            ORDER BY CreatedDate DESC
            LIMIT 10000
        ];

        System.debug('Opportunity records in the org: ' + orgOpportunities.size());
        return orgOpportunities;
    }

    @AuraEnabled(cacheable=true)
    public static Map<String, Integer> getOrgRecordCounts() {
        return new Map<String, Integer>{
            'accounts' => [SELECT COUNT() FROM Account],
            'contacts' => [SELECT COUNT() FROM Contact],
            'opportunities' => [SELECT COUNT() FROM Opportunity]
        };
    }
}
