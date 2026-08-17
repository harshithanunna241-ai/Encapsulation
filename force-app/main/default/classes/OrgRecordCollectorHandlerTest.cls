@IsTest
private class OrgRecordCollectorHandlerTest {
    @IsTest
    static void collectsAccountAndContactRecordsInOrg() {
        Account acc = new Account(Name = 'Test Org Account');
        insert acc;

        Contact con = new Contact(
            LastName = 'Test Contact',
            AccountId = acc.Id
        );
        insert con;

        Opportunity opp = new Opportunity(
            Name = 'Test Opportunity',
            StageName = 'Prospecting',
            CloseDate = Date.today().addDays(30),
            AccountId = acc.Id
        );
        insert opp;

        Test.startTest();
        List<Account> accounts = OrgRecordCollectorHandler.collectOrgRecords();
        List<Contact> contacts = OrgRecordCollectorHandler.collectOrgContacts();
        List<Opportunity> opportunities = OrgRecordCollectorHandler.collectOrgOpportunities();
        Map<String, Integer> counts = OrgRecordCollectorHandler.getOrgRecordCounts();
        Test.stopTest();

        System.assert(!accounts.isEmpty(), 'Expected Account records from the org.');
        System.assert(!contacts.isEmpty(), 'Expected Contact records from the org.');
        System.assert(!opportunities.isEmpty(), 'Expected Opportunity records from the org.');
        System.assert(counts.get('accounts') > 0, 'Expected Account count.');
        System.assert(counts.get('contacts') > 0, 'Expected Contact count.');
        System.assert(counts.get('opportunities') > 0, 'Expected Opportunity count.');
    }

    @IsTest
    static void triggerCollectsAccountsAfterInsert() {
        Test.startTest();
        insert new Account(Name = 'Triggered Org Account');
        Test.stopTest();

        List<Account> accounts = [SELECT Id FROM Account WHERE Name = 'Triggered Org Account'];
        System.assertEquals(1, accounts.size(), 'Trigger should allow the Account insert.');
    }
}
