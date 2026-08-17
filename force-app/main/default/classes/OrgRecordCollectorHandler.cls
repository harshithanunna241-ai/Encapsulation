public with sharing class OrgRecordCollectorHandler {
    public static List<Account> collectOrgRecords() {
        List<Account> orgAccounts = [
            SELECT Id, Name, Phone, Industry, CreatedDate
            FROM Account
            ORDER BY CreatedDate DESC
            LIMIT 10000
        ];

        System.debug('Account records in the org: ' + orgAccounts.size());
        for (Account acc : orgAccounts) {
            System.debug('Account: ' + acc.Id + ' | ' + acc.Name);
        }
        return orgAccounts;
    }

    public static List<Contact> collectOrgContacts() {
        List<Contact> orgContacts = [
            SELECT Id, FirstName, LastName, Email, AccountId, CreatedDate
            FROM Contact
            ORDER BY CreatedDate DESC
            LIMIT 10000
        ];

        System.debug('Contact records in the org: ' + orgContacts.size());
        return orgContacts;
    }
}
